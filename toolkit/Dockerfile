ARG PYTHON_BASE
FROM ${PYTHON_BASE}
WORKDIR /app
COPY dockline.py /app/dockline.py
USER 10001:10001
EXPOSE 8080
CMD ["python", "/app/dockline.py"]
