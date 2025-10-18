set -e
echo "🔁 Retraining model..."
python3 model/train.py
docker build -t registry.gitlab.com/yourname/aiops-quality:latest .
docker push registry.gitlab.com/yourname/aiops-quality:latest
echo "✅ New model trained and image pushed!"
