from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from sqlalchemy import create_engine
from secrets import choice
from random import choice
from config import conf

_replica_names = [db_name for db_name in conf.DATABASE_CREDS if db_name.casefold().startswith("replica")]
_database_template = "postgresql://{user}:{password}@{host}:{port}/{database}"


def create_engine_alchemy(conn_string, is_latin):
    """
        creates database session using SQL Alchemy
    """

    engine = None

    if is_latin:
        engine = create_engine(
            conn_string, 
            echo = conf.DEBUG, 
            pool_size = conf.POOL_SIZE, 
            client_encoding = 'latin1', 
            pool_pre_ping = True, 
            poolclass = QueuePool, 
            max_overflow = conf.DB_MAX_OVERFLOW,
            isolation_level="AUTOCOMMIT",
        )

    else:
        engine = create_engine(
            conn_string, 
            echo = conf.DEBUG, 
            pool_size = conf.POOL_SIZE, 
            pool_pre_ping = True, 
            poolclass = QueuePool, 
            max_overflow = conf.DB_MAX_OVERFLOW,
            isolation_level="AUTOCOMMIT",
        )

    return engine


def get_session(engine, autocommit = False, autoflush = False):
    Session = sessionmaker(bind=engine, autocommit=True, autoflush=autoflush)
    return Session()


conn_strings = {
    db_name:_database_template.format_map(
        dict(
            host = db_conf.get("DATABASE_HOST").strip('"'),
            port = db_conf.get("DATABASE_PORT"),
            user = db_conf.get("DATABASE_USER"),
            password = db_conf.get("DATABASE_PASSWORD"),
            database = db_conf.get("DATABASE_NAME")
        )
    ) for db_name,db_conf in conf.DATABASE_CREDS.items()
}

if _replica_names:
    random_replica = choice(_replica_names)
    is_latin = True

    engine = create_engine_alchemy(
        conn_string = conn_strings[random_replica],
        is_latin = is_latin
    )

else:
    random_replica = None
    engine = None
    is_latin = True

Session = sessionmaker(bind = engine, autocommit = True, autoflush = False)


class DBConnections:
    """
        A Singleton connection provider so only single connection is established.
    """

    _replica_names = [db_name for db_name in conf.DATABASE_CREDS if db_name.casefold().startswith("replica")]
    _database_template = "postgresql://{user}:{password}@{host}:{port}/{database}"

    def __init__(self, latin=False) -> None:
        self.is_latin = latin

        try:
            self.conn_strings = {
                db_name:self._database_template.format_map(
                    dict(
                        host = db_conf.get("DATABASE_HOST").strip('"'),
                        port = db_conf.get("DATABASE_PORT"),
                        user = db_conf.get("DATABASE_USER"),
                        password = db_conf.get("DATABASE_PASSWORD"),
                        database = db_conf.get("DATABASE_NAME")
                    )
                ) for db_name,db_conf in conf.DATABASE_CREDS.items()
            }

            self.connections = {db_name:self.create_engine_alchemy(conn_string) for db_name,conn_string in self.conn_strings.items()}
            self.conn = self.create_engine_alchemy(self.conn_strings[choice(self._replica_names)])

        except Exception as e:
            print("DATABASE ERROR : ",e)

    def get_random_replica_conn_str(self):
        return self.conn_strings[choice(self._replica_names)]

    def get_writable_conn(self):
        return self.conn_strings.get('primary')

    def __str__(self) -> str:
        return f"""db object"""

    def __getitem__(self, item):
        return self.connections.get(item, self.connections[choice(self._replica_names)])

    def __iter__(self):
        return iter(self.connections)
    
    def __call__(self):
        return self.get_session(engine = self[choice(self._replica_names)])

    def create_engine_alchemy(self,conn_string):
        """
            creates database session using SQL Alchemy
        """

        engine = None

        if self.is_latin:
            engine = create_engine(conn_string, echo=False, pool_size= conf.POOL_SIZE, client_encoding = 'latin1', pool_pre_ping=True ,echo_pool="debug", poolclass = QueuePool, max_overflow=60, pool_recycle=3600)

        else:
            engine = create_engine(conn_string, echo=False, pool_size= conf.POOL_SIZE, pool_pre_ping = True, echo_pool="debug", poolclass = QueuePool, max_overflow= 60, pool_recycle=3600)

        return engine

    @staticmethod
    def get_session(engine, autocommit = False, autoflush = False):
        Session = sessionmaker(bind=engine, autocommit=autocommit, autoflush=autoflush)
        return Session()


def get_db_session():
    db = None

    try:
        db = Session()
        yield db

    except Exception as e:
        db.rollback()

    finally:
        if db:
            db.close()


def get_db_session_latin():
    db = None

    try:
        db = Session()
        yield db

    except Exception as e:
        db.rollback()

    finally:
        if db:
            db.close()
