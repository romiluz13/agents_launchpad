#!/bin/bash
# Run MongoDB locally with Docker (default user: mongoadmin, password: REMOVED_SECRET)
docker run -d \
  --name local-mongo \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=mongoadmin \
  -e MONGO_INITDB_ROOT_PASSWORD=REMOVED_SECRET \
  mongo 