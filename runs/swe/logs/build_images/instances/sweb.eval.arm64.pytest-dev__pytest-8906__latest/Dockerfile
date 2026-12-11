FROM --platform=linux/arm64/v8 sweb.env.py.arm64.b7ce4be3b3c35f68c61248:latest

COPY ./setup_repo.sh /root/
RUN sed -i -e 's/\r$//' /root/setup_repo.sh
RUN /bin/bash /root/setup_repo.sh

WORKDIR /testbed/
