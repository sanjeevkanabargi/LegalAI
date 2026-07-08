terraform {
  required_version = ">= 1.5.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# GKE Cluster
resource "google_container_cluster" "legal_ai_cluster" {
  name               = "legal-ai-cluster"
  location           = var.region
  remove_default_node_pool = true
  initial_node_count = 1
}

resource "google_container_node_pool" "legal_ai_nodes" {
  name       = "legal-ai-node-pool"
  location   = var.region
  cluster    = google_container_cluster.legal_ai_cluster.name
  node_count = 3
  
  node_config {
    machine_type = "e2-medium"
    preemptible  = false
  }
}

# Cloud SQL for PostgreSQL
resource "google_sql_database_instance" "postgres" {
  name             = "legal-ai-postgres"
  database_version = "POSTGRES_16"
  region           = var.region
  
  settings {
    tier = "db-f1-micro"
  }
}

# Cloud Storage for Object Storage
resource "google_storage_bucket" "legal_ai_documents" {
  name          = "legal-ai-documents-${var.project_id}"
  location      = var.region
  force_destroy = true
}