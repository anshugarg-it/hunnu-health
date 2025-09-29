from importlib import import_module
import os


def create_app_structure(app_name):
    assert app_name,"Application name must be provided"
    path = f"./apps/{app_name}"

    try:
        os.mkdir(path)

    except FileExistsError as e:
        print("App with same name already exists")

    except Exception as e:
        print(f"Unable to create app reason -> {e}")


def start_dbshell(db_creds):
    command = f"export PGPASSWORD={db_creds['DATABASE_PASSWORD']};export PSQL_EDITOR='/usr/bin/vi'; psql -h {db_creds['DATABASE_HOST']} -p {db_creds['DATABASE_PORT']} -U{db_creds['DATABASE_USER']} -d {db_creds['DATABASE_NAME']} --set PROMPT1='%[%033[0;36m%]%(LOCAL) %[%033[0m%]%/%R%# ' --set PROMPT2='...  ' -P expanded=auto"
    os.system(command)


def start_shell():
    os.system("python")


def run_test(case):
    app_name = case.split()[0]
    test_case = case.split()[-1]

    test_path = f"apps.{app_name}.test"
    test_module = import_module(test_path)
    test_func = getattr(test_module,test_case)

    try:
        test_func()

    except Exception as e:
        print("TEST CASE FAILED")

    else:
        print("TEST CASE PASSED")
