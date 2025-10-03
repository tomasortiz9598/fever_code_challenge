
.PHONY: help install-deps check-docker check-docker-compose check-pipenv install-docker install-docker-compose install-pipenv run clean

# Default target
help:
	@echo "Available targets:"
	@echo "  run          - Install dependencies and start the application"
	@echo "  install-deps - Install all required dependencies"
	@echo "  clean        - Clean up Docker containers and volumes"
	@echo "  help         - Show this help message"

# Main target - install dependencies and run the application
run: install-deps
	@echo "Starting application with docker-compose..."
	docker-compose up

# Install all dependencies
install-deps: check-docker check-docker-compose check-pipenv
	@echo "All dependencies are installed and ready!"

# Check if Docker is installed
check-docker:
	@if ! command -v docker >/dev/null 2>&1; then \
		echo "Docker not found. Installing Docker..."; \
		$(MAKE) install-docker; \
	else \
		echo "Docker is already installed: $$(docker --version)"; \
	fi

# Check if Docker Compose is installed
check-docker-compose:
	@if ! command -v docker-compose >/dev/null 2>&1; then \
		echo "Docker Compose not found. Installing Docker Compose..."; \
		$(MAKE) install-docker-compose; \
	else \
		echo "Docker Compose is already installed: $$(docker-compose --version)"; \
	fi

# Check if pipenv is installed
check-pipenv:
	@if ! command -v pipenv >/dev/null 2>&1; then \
		echo "pipenv not found. Installing pipenv..."; \
		$(MAKE) install-pipenv; \
	else \
		echo "pipenv is already installed: $$(pipenv --version)"; \
	fi

# Install Docker (macOS and Linux)
install-docker:
	@echo "Installing Docker..."
	@if [[ "$$(uname -s)" == "Darwin" ]]; then \
		echo "macOS detected. Please install Docker Desktop from https://www.docker.com/products/docker-desktop/"; \
		echo "Or install via Homebrew: brew install --cask docker"; \
		echo "After installation, please restart your terminal and run 'make run' again."; \
		exit 1; \
	elif [[ "$$(uname -s)" == "Linux" ]]; then \
		echo "Linux detected. Installing Docker..."; \
		curl -fsSL https://get.docker.com -o get-docker.sh; \
		sudo sh get-docker.sh; \
		sudo usermod -aG docker $$USER; \
		rm get-docker.sh; \
		echo "Docker installed. Please log out and log back in, then run 'make run' again."; \
		exit 1; \
	else \
		echo "Unsupported operating system. Please install Docker manually."; \
		exit 1; \
	fi

# Install Docker Compose
install-docker-compose:
	@echo "Installing Docker Compose..."
	@if [[ "$$(uname -s)" == "Darwin" ]]; then \
		if command -v brew >/dev/null 2>&1; then \
			brew install docker-compose; \
		else \
			echo "Homebrew not found. Please install Docker Compose manually."; \
			exit 1; \
		fi; \
	elif [[ "$$(uname -s)" == "Linux" ]]; then \
		sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$$(uname -s)-$$(uname -m)" -o /usr/local/bin/docker-compose; \
		sudo chmod +x /usr/local/bin/docker-compose; \
	else \
		echo "Unsupported operating system. Please install Docker Compose manually."; \
		exit 1; \
	fi

# Install pipenv
install-pipenv:
	@echo "Installing pipenv..."
	@if command -v pip3 >/dev/null 2>&1; then \
		pip3 install pipenv; \
	elif command -v pip >/dev/null 2>&1; then \
		pip install pipenv; \
	else \
		echo "pip not found. Please install Python and pip first."; \
		exit 1; \
	fi

# Clean up Docker containers and volumes
clean:
	@echo "Cleaning up Docker containers and volumes..."
	docker-compose down -v
	docker system prune -f
