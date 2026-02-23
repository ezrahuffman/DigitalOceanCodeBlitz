## General
* use postgres on dev data base
* app platform
* github actions
* is ingest (Digital Ocean app platform thing) worth integrating
* pytest

* had to update python version from 3.9 to 3.14 to be compatible with DO app platform

## Scaling
* TODO: cache
* TODO: seperate services (i.e. generate url could be its own service)
* TODO: allow for temperary shortened urls (and have a service to clean them out of db)
* TODO: use HashIds of sequential id at scale instead of random selection of 7 characters