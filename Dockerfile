FROM python

WORKDIR /app
COPY requirements.txt requirements.txt
COPY create_db.py create_db.py

RUN pip install -r requirements.txt

ENTRYPOINT [ "python","create_db.py" ]
