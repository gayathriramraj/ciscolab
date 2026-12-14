FROM inventory-django:k8s-lab
WORKDIR /directory
COPY api.py index.html ./
ARG RELEASE=v1
ENV RELEASE=$RELEASE
EXPOSE 8080
CMD ["python", "-u", "api.py"]
