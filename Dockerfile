from python:3.13
COPY ./VT /fastapi
WORKDIR /fastapi
RUN pip install poetry
RUN poetry install
RUN poetry show --tree
RUN poetry shell
CMD ["uvicorn", "main:app", "--host", "127.0.0.1", "--port", "23333"]