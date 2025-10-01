# 1. Create KIND cluster
kind create cluster --config=kind-config.yaml

# 2. Install Ingress-Nginx
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml

# 3. Wait for Ingress to be ready
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=90s

# 4. Load your Docker image into KIND
kind load docker-image hivebox:api --name hivebox-cluster

# 5. Apply Kubernetes manifests
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f ingress.yaml

# 6. Add to /etc/hosts
echo "127.0.0.1 hivebox.local" | sudo tee -a /etc/hosts

# 7. Test the application
curl http://hivebox.local/version
curl http://hivebox.local/temperature
curl http://hivebox.local/metrics