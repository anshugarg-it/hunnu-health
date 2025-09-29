from dotenv import load_dotenv
from apps import create_app
import uvicorn as server
from manager import *
import argparse
import os

load_dotenv()

app,settings = create_app(config=os.getenv("ENV"))


if __name__ == '__main__' and os.getenv('DEV_MODE'):

    parser = argparse.ArgumentParser()

    parser.add_argument("-runserver", help="to run the server", default=False)
    parser.add_argument("-port", help="to select the port for server", default="8000")
    parser.add_argument("-hotreload", help="for auto refresh on change", default="True")

    parser.add_argument("-test", help="to run testcases, app name and test case function name needs to be given i.e. 'analytics test_cases'", default="")
    parser.add_argument("-createapp", help="to create the fastapi app, name must be given")
    parser.add_argument("-dbshell", help="to start dbshell with primary db")
    parser.add_argument("-shell", help="to start python shell")

    args=parser.parse_args()

    if args.runserver:
        server.run(
            "main:app", 
            host='0.0.0.0', 
            port=eval(args.port), 
            reload=eval(args.hotreload),
        )

    elif args.test:
        run_test(args.test)

    elif args.createapp:
        create_app_structure(args.createapp)

    elif args.dbshell:
        start_dbshell(settings.DATABASE_CREDS['primary'])

    elif args.shell:
        start_shell()

    else:
        print("no action supplied")
