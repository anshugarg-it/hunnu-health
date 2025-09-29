FROM python:3.10.7-alpine

RUN mkdir -p /opt/repo

WORKDIR /opt/repo

COPY . /opt/repo/

RUN pip install --no-cache-dir -r /opt/repo/requirements.txt

# CMD ["python", "main.py", "-runserver","true","-port", "8000"]
CMD ["gunicorn","main:app","--workers","8","--worker-class","uvicorn.workers.UvicornWorker","--bind","0.0.0.0:8000","--access-logfile","./access.log","--timeout","300"]
# CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
