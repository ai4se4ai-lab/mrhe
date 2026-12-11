FROM --platform=linux/arm64/v8 sweb.env.py.arm64.0f99bce2750f3109957bec:latest

COPY ./setup_repo.sh /root/
RUN sed -i -e 's/\r$//' /root/setup_repo.sh
RUN /bin/bash /root/setup_repo.sh

WORKDIR /testbed/
