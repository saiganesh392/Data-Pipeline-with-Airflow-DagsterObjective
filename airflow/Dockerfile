FROM apache/airflow:2.7.1

USER root


COPY scripts/start_airflow.sh /opt/airflow/scripts/start_airflow.sh


RUN chmod +x /opt/airflow/scripts/start_airflow.sh

USER airflow

RUN pip install --no-cache-dir \
    requests \
    psycopg2-binary
