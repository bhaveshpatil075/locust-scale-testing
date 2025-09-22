# 🚀 Distributed Locust Load Testing with Docker Compose

This setup provides a complete distributed Locust load testing environment with monitoring using Docker Compose.

## 🏗️ Architecture

- **Locust Master**: Coordinates test execution and provides web UI
- **Locust Workers**: Execute the actual load tests (3 workers by default)
- **Prometheus**: Collects and stores metrics
- **Grafana**: Provides monitoring dashboards
- **Target App**: Sample application for testing (optional)

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- Git (optional, for cloning)

### 1. Start the Environment

```bash
# Start all services
docker-compose up --build -d

# Or use the helper script (Linux/Mac)
chmod +x scripts/start.sh
./scripts/start.sh
```

### 2. Access the Services

- **Locust Web UI**: http://localhost:8089
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Target App**: http://localhost:3000

### 3. Run a Load Test

1. Open http://localhost:8089 in your browser
2. Set target host to: `http://target-app:80`
3. Configure:
   - Number of users: 100
   - Spawn rate: 10 users/second
   - Host: `http://target-app:80`
4. Click "Start swarming"

## 📊 Monitoring

### Grafana Dashboard
- Access: http://localhost:3000
- Login: admin/admin
- Pre-configured dashboard: "Locust Load Testing Dashboard"

### Prometheus Metrics
- Access: http://localhost:9090
- Key metrics:
  - `locust_requests_total`
  - `locust_response_time_bucket`
  - `locust_users`
  - `locust_failures_total`

## 🔧 Configuration

### Scaling Workers
```bash
# Scale to 5 workers
docker-compose up --scale locust-worker-1=5 -d

# Scale specific workers
docker-compose up --scale locust-worker-1=3 --scale locust-worker-2=2 -d
```

### Custom Locust Files
Place your custom locust files in:
- `locust_scripts/` - Main locust files
- `flows/` - Flow-based test files

### Environment Variables
Key environment variables you can customize:

```yaml
environment:
  - LOCUST_MASTER_HOST=locust-master
  - LOCUST_MASTER_PORT=5557
  - LOCUST_WEB_HOST=0.0.0.0
  - LOCUST_WEB_PORT=8089
  - LOCUST_CSV=results
  - LOCUST_HTML=results/report.html
```

## 📁 Project Structure

```
├── docker-compose.yml          # Main compose file
├── docker-compose.override.yml # Development overrides
├── Dockerfile                  # Locust container image
├── .dockerignore              # Docker ignore file
├── locust_scripts/            # Locust test files
├── flows/                     # Flow-based tests
├── lib/                       # Utility libraries
├── generated/                 # Generated test files
├── prometheus/                # Prometheus configuration
├── dashboards/                # Grafana dashboards
├── target-app/                # Sample target application
├── scripts/                   # Helper scripts
└── results/                   # Test results (created automatically)
```

## 🛠️ Commands

### Basic Operations
```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f locust-master
docker-compose logs -f locust-worker-1

# Stop services
docker-compose down

# Rebuild and start
docker-compose up --build -d
```

### Development
```bash
# Start with development overrides
docker-compose -f docker-compose.yml -f docker-compose.override.yml up -d

# Scale workers
docker-compose up --scale locust-worker-1=5 -d

# View specific service logs
docker-compose logs -f locust-master
```

### Cleanup
```bash
# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

## 📈 Performance Tuning

### Worker Scaling
- Start with 3-5 workers
- Monitor CPU and memory usage
- Scale based on your system resources
- Each worker can handle ~1000-2000 users

### Resource Limits
Add resource limits to docker-compose.yml:

```yaml
services:
  locust-worker-1:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
```

### Network Optimization
- Use `--network=host` for better performance
- Consider using `--no-web` for headless mode
- Use `--csv` for better data collection

## 🐛 Troubleshooting

### Common Issues

1. **Workers not connecting to master**
   - Check network connectivity
   - Verify LOCUST_MASTER_HOST environment variable
   - Check firewall settings

2. **High memory usage**
   - Reduce number of workers
   - Add memory limits
   - Use `--no-web` mode

3. **Slow performance**
   - Check target application performance
   - Monitor system resources
   - Consider using `--headless` mode

### Debug Commands
```bash
# Check container status
docker-compose ps

# Check logs
docker-compose logs locust-master
docker-compose logs locust-worker-1

# Check network
docker network ls
docker network inspect locust-scale-testing_locust-network

# Check resource usage
docker stats
```

## 📚 Additional Resources

- [Locust Documentation](https://docs.locust.io/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with the Docker setup
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
