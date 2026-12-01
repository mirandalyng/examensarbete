FROM python:3.13-slim


# puts in app folder in the root and changes my directory to /app (linux starts with /)
WORKDIR /app/

# /app/backend, but I'm still in /app
COPY backend backend

# the database that api.py reads from ../duckdb/warehouse.duckdb
COPY duckdb/warehouse.duckdb duckdb/warehouse.duckdb

# insteed of installing a package -> keep structure as it is for the imports
ENV PYTHONPATH=/app/backend

# installed uv
RUN pip install --no-cache-dir uv

# change directory to where api.py is (../duckdb then resolves to /app/duckdb)
WORKDIR /app/backend 

# install packages
RUN uv sync --no-dev

# runs the api
CMD ["uv", "run", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]


