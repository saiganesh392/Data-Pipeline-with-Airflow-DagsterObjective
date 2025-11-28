#!/bin/bash

airflow db migrate

airflow users create \
   --username admin \
   --password admin \
   --firstname Veera \
   --lastname Ganesh \
   --role Admin \
   --email admin@example.com

airflow scheduler &
exec airflow webserver
