\# FixMyCampus



AI-powered campus issue reporting. Students report problems (broken lights, furniture, wifi and so on). The system classifies each report with ML, detects duplicates and supports semantic search.



Final project for Professional Training 2 (Intermediate Level).



\## Architecture



| Service  | Technology                         | Port (host) |

|----------|------------------------------------|-------------|

| frontend | React (Vite) served by nginx       | 3000        |

| backend  | FastAPI (Python)                   | 8000        |

| ml       | FastAPI + scikit-learn, sentence-transformers | 8001 |

| db       | PostgreSQL 16                      | 5432        |



The browser only talks to the frontend. nginx forwards `/api/...` to the backend, and the backend calls the ML service at `http://ml:8001` over the Docker network.



\## Requirements



\- Git

\- Docker Desktop (with Docker Compose v2)



\## Run



```bash

git clone https://github.com/Fahim-web789/FixMyCampus.git

cd FixMyCampus

docker compose up -d --build

```



Open http://localhost:3000



The first build is slow because it downloads PyTorch (CPU build). Later builds use the Docker cache.



\## Check that everything works



```bash

docker compose ps

curl http://localhost:3000/api/health

```



Expected: `{"status":"ok","ml\_service":"healthy"}`



\## Configuration



Environment variables are set in `docker-compose.yml`:



\- `DATABASE\_URL`: `postgresql://postgres:postgres@db:5432/ticketdb`

\- `ML\_SERVICE\_URL`: `http://ml:8001`

\- `CORS\_ORIGINS`: `http://localhost:3000`



Examples of per-service settings are in `backend/.env.example` and `ml-service/.env.example`.



\## Useful commands



```bash

docker compose logs -f backend    # follow logs of one service

docker compose down               # stop (database data is kept)

docker compose down -v            # stop and delete the database data

docker compose up -d --build frontend   # rebuild one service

```



\## Troubleshooting



\- \*\*Cannot pull images (Docker Hub blocked, e.g. in China):\*\* add a registry mirror in Docker Desktop, Settings, Docker Engine, `"registry-mirrors"`.

\- \*\*Port already in use:\*\* stop the program using ports 3000, 8000, 8001 or 5432, or change the left side of the port mapping in `docker-compose.yml`.

\- \*\*"Cannot reach the server" in the web page:\*\* run `docker compose logs backend frontend` and check that all four containers are running.



\## Team



| Member | Role |

|--------|------|

| Nafis  | Frontend |

| Mamun  | Backend |

| Fahim  | Machine Learning |

| Mirwais | DevOps and Integration |

