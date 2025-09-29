FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    subread \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy script
COPY main.py .

# Create input/output/reference dirs
ENV INPUT_DIR=/app/data/input \
    OUTPUT_DIR=/app/data/output \
    RESOURCES_DIR=/app/data/resources

RUN mkdir -p /app/data/input /app/data/output


# Set entry point
CMD ["python3", "main.py"]
