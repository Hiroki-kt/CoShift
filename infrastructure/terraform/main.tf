# GCP Infrastructure for Shift Scheduling MVP

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Variables
variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

# Cloud SQL PostgreSQL instance
resource "google_sql_database_instance" "main" {
  name             = "shift-scheduling-db"
  database_version = "POSTGRES_17"
  region           = var.region

  settings {
    tier = "db-f1-micro"
    
    backup_configuration {
      enabled    = true
      start_time = "03:00"
    }
    
    ip_configuration {
      ipv4_enabled = true
      authorized_networks {
        name  = "all"
        value = "0.0.0.0/0"
      }
    }
  }

  deletion_protection = false
}

# Database
resource "google_sql_database" "database" {
  name     = "shift_scheduling"
  instance = google_sql_database_instance.main.name
}

# Database user
resource "google_sql_user" "user" {
  name     = "postgres"
  instance = google_sql_database_instance.main.name
  password = "postgres"
}

# Secret Manager secrets
resource "google_secret_manager_secret" "database_url" {
  secret_id = "database-url"

  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_version" "database_url" {
  secret = google_secret_manager_secret.database_url.id
  secret_data = "postgresql://postgres:postgres@${google_sql_database_instance.main.private_ip_address}:5432/shift_scheduling"
}

resource "google_secret_manager_secret" "vertex_ai_project_id" {
  secret_id = "vertex-ai-project-id"

  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_version" "vertex_ai_project_id" {
  secret = google_secret_manager_secret.vertex_ai_project_id.id
  secret_data = var.project_id
}

# IAM service account for Cloud Run
resource "google_service_account" "cloud_run_sa" {
  account_id   = "shift-scheduling-sa"
  display_name = "Shift Scheduling Service Account"
}

# IAM bindings
resource "google_project_iam_member" "cloud_run_sa_cloudsql_client" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.cloud_run_sa.email}"
}

resource "google_project_iam_member" "cloud_run_sa_secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.cloud_run_sa.email}"
}

resource "google_project_iam_member" "cloud_run_sa_vertex_ai_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.cloud_run_sa.email}"
}

# Cloud Run service for backend
resource "google_cloud_run_v2_service" "backend" {
  name     = "shift-scheduling-backend"
  location = var.region

  template {
    service_account = google_service_account.cloud_run_sa.email
    
    containers {
      image = "gcr.io/${var.project_id}/shift-scheduling-backend"
      
      ports {
        container_port = 8000
      }
      
      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.database_url.secret_id
            version = "latest"
          }
        }
      }
      
      env {
        name = "VERTEX_AI_PROJECT_ID"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.vertex_ai_project_id.secret_id
            version = "latest"
          }
        }
      }
      
      resources {
        limits = {
          cpu    = "1"
          memory = "2Gi"
        }
      }
    }
  }
}

# Cloud Run service for frontend
resource "google_cloud_run_v2_service" "frontend" {
  name     = "shift-scheduling-frontend"
  location = var.region

  template {
    containers {
      image = "gcr.io/${var.project_id}/shift-scheduling-frontend"
      
      ports {
        container_port = 80
      }
      
      env {
        name  = "NEXT_PUBLIC_API_URL"
        value = google_cloud_run_v2_service.backend.uri
      }
      
      resources {
        limits = {
          cpu    = "0.5"
          memory = "512Mi"
        }
      }
    }
  }
}

# IAM policy for Cloud Run services
resource "google_cloud_run_service_iam_policy" "backend_policy" {
  location = google_cloud_run_v2_service.backend.location
  service  = google_cloud_run_v2_service.backend.name

  policy_data = data.google_iam_policy.public_access.policy_data
}

resource "google_cloud_run_service_iam_policy" "frontend_policy" {
  location = google_cloud_run_v2_service.frontend.location
  service  = google_cloud_run_v2_service.frontend.name

  policy_data = data.google_iam_policy.public_access.policy_data
}

data "google_iam_policy" "public_access" {
  binding {
    role = "roles/run.invoker"
    members = [
      "allUsers",
    ]
  }
}

# Outputs
output "backend_url" {
  value = google_cloud_run_v2_service.backend.uri
}

output "frontend_url" {
  value = google_cloud_run_v2_service.frontend.uri
}

output "database_connection_name" {
  value = google_sql_database_instance.main.connection_name
}
