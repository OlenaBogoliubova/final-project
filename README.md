# AI Quality Monitoring

## Опис інфраструктури
Проєкт реалізує повний AIOps-пайплайн для ML-моделі:

- **FastAPI** (`app/main.py`) — inference-сервіс, завантажує `model/model.pkl` при старті. Endpoint: `POST /predict`. `/metrics` для Prometheus.  
- **Drift Detector** (`app/drift_detector.py`) — Alibi Detect (KSDrift) з референсними даними `model/ref_data.npy`. Повертає `"drift"` / `"no_drift"`.  
- **Модель та retrain** (`model/train.py`, `model/retrain.sh`) — тренування моделі та збереження артефактів. Shell-скрипт будує Docker-образ і пушить у Registry.  
- **Helm-чарт** (`helm/`) — Deployment, Service, ServiceMonitor (Prometheus), ConfigMap.  
- **ArgoCD** (`argocd/application.yaml`) — авто-синхронізація Helm-чарту з Git.  
- **Prometheus & Grafana** — метрики сервісу (requests, latency, drift).  
- **Loki / Promtail** — логування stdout подів (опціонально).  
- **GitLab CI** (`.gitlab-ci.yml`) — job `train-model` запускає `retrain.sh`, можна вручну або через webhook.

## Передумови / вимоги
- Python3, pip, docker, kubectl, helm, argocd CLI (опціонально), minikube або доступ до k8s.  
- GitLab Registry або Container Registry з правами пушу.  
- GitLab репозиторій з CI/CD.  
- Prometheus + Grafana у кластері.  
- (Опційно) Loki + Promtail для збору логів.  
- Docker Registry credentials для CI/CD.

## Запуск проєкту локально
1. Клонування репозиторію:

git clone https://gitlab.com/yourname/aiops-quality-project.git
cd aiops-quality-project

2. Встановлення залежностей:

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

3. Ініціалізація моделі:

python3 model/train.py
# створить model/model.pkl та model/ref_data.npy

4. Запуск API:

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Перевірка:

Swagger UI: http://localhost:8000/docs

Метрики Prometheus: http://localhost:8000/metrics

5. Деплой в Kubernetes (Helm + ArgoCD)
Helm локально / Minikube
eval $(minikube -p minikube docker-env)
docker build -t registry.gitlab.com/yourname/aiops-quality:latest .
docker push registry.gitlab.com/yourname/aiops-quality:latest
helm upgrade --install ai-quality ./helm --namespace ai-quality --create-namespace

6. ArgoCD (GitOps)
kubectl apply -f argocd/application.yaml

Авто-синхронізація Helm-чарту (syncPolicy.automated).
Перевірити статус у UI ArgoCD.

8. Протестувати запит
Локально:
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [0.1, 0.2, 0.3, 0.4]}' | jq

Очікувано:

{
  "prediction": 1,
  "drift_status": "no_drift"
}

Kubernetes (port-forward):
kubectl port-forward svc/ai-quality-service 8000:8000 -n ai-quality

9. Перевірити логування
kubectl get pods -n ai-quality
kubectl logs <pod-name> -n ai-quality

Логи повинні містити:

Input: [0.1,0.2,0.3,0.4] | Prediction: 1
Drift detected!

Через Loki / Grafana: {app="ai-quality"}.

9. Перевірити спрацювання детектора дрейфу

Надсилаємо “дрифтовий” запит:

curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [100, 100, 100, 100]}' | jq

Перевіряємо логи:

kubectl logs <pod> -n ai-quality | grep "Drift detected"

Очікувано: "drift_status": "drift" та Drift detected!.

10. Перевірити, що retrain-пайплайн працює

У GitLab → CI/CD → Pipelines → Job train-model → Run manually.

Job виконує:

model/retrain.sh → python model/train.py

docker build → docker push

Логи job повинні містити:

Model trained and saved.
Successfully built / Pushed image

ArgoCD автоматично оновлює Deployment.

11. Оновити модель
Через GitLab CI

Запустити job train-model → новий Docker-образ → ArgoCD / Helm деплой автоматично.

Локально + Helm upgrade
python3 model/train.py
docker build -t registry.gitlab.com/yourname/aiops-quality:mytag .
docker push registry.gitlab.com/yourname/aiops-quality:mytag
helm upgrade --install ai-quality ./helm --namespace ai-quality
kubectl rollout status deployment/ai-quality -n ai-quality
kubectl logs -l app=ai-quality -n ai-quality