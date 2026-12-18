terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = ">= 4.9, < 5.0" }
  }
  # backend "azurerm" {}   # copy backend.tf.example to backend.tf: resource_group_name, storage_account_name, container_name, key
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}
