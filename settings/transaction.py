from psycopg2 import ProgrammingError
from .db_config import DBConnections

DEFAULT_DB_ALIAS = "primary"


class TransactionManagementError(ProgrammingError):
    """
    This exception is thrown when transaction management is used improperly.
    """
    pass


def get_connection(using=None):
    """
    Get a database connection by name, or the default database connection
    if no name is provided. This is a private API.
    """

    db_obj = DBConnections()

    if using is None:
        using = DEFAULT_DB_ALIAS

    db_conn = db_obj[using]
    DBConnections.get_session(db_conn)

    return db_conn


def get_autocommit(using='primary'):
    """
    Get the autocommit status of the connection.
    """
    return get_connection(using).get_autocommit()


def set_autocommit(autocommit, using='primary'):
    """
    Set the autocommit status of the connection.
    """
    return get_connection(using).set_autocommit(autocommit)


def commit(using='primary'):
    """
    Commits a transaction.
    """
    get_connection(using).commit()


def rollback(using='primary'):
    """
    Rolls back a transaction.
    """
    get_connection(using).rollback()


def savepoint(using='primary'):
    """
    Creates a savepoint (if supported and required by the backend) inside the
    current transaction. Returns an identifier for the savepoint that will be
    used for the subsequent rollback or commit.
    """
    return get_connection(using).savepoint()


def savepoint_rollback(sid, using=None):
    """
    Rolls back the most recent savepoint (if one exists). Does nothing if
    savepoints are not supported.
    """
    get_connection(using).savepoint_rollback(sid)


def savepoint_commit(sid, using=None):
    """
    Commits the most recent savepoint (if one exists). Does nothing if
    savepoints are not supported.
    """
    get_connection(using).savepoint_commit(sid)


def clean_savepoints(using=None):
    """
    Resets the counter used to generate unique savepoint ids in this thread.
    """
    get_connection(using).clean_savepoints()


def get_rollback(using=None):
    """
    Gets the "needs rollback" flag -- for *advanced use* only.
    """
    return get_connection(using).get_rollback()


def set_rollback(rollback, using=None):
    """
    Sets or unsets the "needs rollback" flag -- for *advanced use* only.

    When `rollback` is `True`, it triggers a rollback when exiting the
    innermost enclosing atomic block that has `savepoint=True` (that's the
    default). Use this to force a rollback without raising an exception.

    When `rollback` is `False`, it prevents such a rollback. Use this only
    after rolling back to a known-good state! Otherwise, you break the atomic
    block and data corruption may occur.
    """
    return get_connection(using).set_rollback(rollback)


def on_commit(func, using=None):
    """
    Register `func` to be called when the current transaction is committed.
    If the current transaction is rolled back, `func` will not be called.
    """
    get_connection(using).on_commit(func)


#################################
# Decorators / context managers #
#################################

class Atomic:
    """
    This class guarantees the atomic execution of a given block.

    An instance can be used either as a decorator or as a context manager.

    When it's used as a decorator, __call__ wraps the execution of the
    decorated function in the instance itself, used as a context manager.

    When it's used as a context manager, __enter__ creates a transaction or a
    savepoint, depending on whether a transaction is already in progress, and
    __exit__ commits the transaction or releases the savepoint on normal exit,
    and rolls back the transaction or to the savepoint on exceptions.

    It's possible to disable the creation of savepoints if the goal is to
    ensure that some code runs within a transaction without creating overhead.

    A stack of savepoints identifiers is maintained as an attribute of the
    connection. None denotes the absence of a savepoint.

    This allows reentrancy even if the same AtomicWrapper is reused. For
    example, it's possible to define `oa = atomic('other')` and use `@oa` or
    `with oa:` multiple times.

    Since database connections are thread-local, this is thread-safe.

    This is a private API.
    """

    def __init__(self, using, savepoint,**kwargs):
        self.using = using
        self.savepoint = savepoint

        for i in kwargs:
            value = kwargs.get(i)

            if i.lower() == 'user_id' and (value == None or int(value) == 0):
                setattr(self , i , 0)

            elif value:
                setattr(self , i , value)

    def __enter__(self):
        self.session = get_connection(self.using)
        self.session.execute("SET default_transaction_read_only TO false")

        if hasattr(self,'user_id'):
            self.session.execute("SET general.employee TO  %s" , (self.user_id,))

        self.custom_cursor = self.session
        self.session.begin()

        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if hasattr(self,'user_id'):
            self.session.execute("RESET general.employee ")

        self.session.execute("SET default_transaction_read_only TO true")


def atomic(using='primary', savepoint=True,**kwargs):
    if callable(using):
        return Atomic(DEFAULT_DB_ALIAS,savepoint,**kwargs)(using)

    else:
        return Atomic(using,savepoint,**kwargs)
