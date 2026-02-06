ARG BUILD_FROM
FROM $BUILD_FROM

# Install Python, pip and jq for config parsing
RUN apk add --no-cache python3 py3-pip py3-virtualenv jq

# Create app directory
WORKDIR /app

# Create virtual environment and install dependencies
COPY requirements.txt .
RUN python3 -m venv /app/venv && \
    /app/venv/bin/pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY index.html .
COPY history.html .
COPY info.html .
COPY run.sh /

# Make run script executable
RUN chmod a+x /run.sh

ENTRYPOINT ["/run.sh"]
