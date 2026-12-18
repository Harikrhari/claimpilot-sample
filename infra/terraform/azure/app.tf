resource "azurerm_container_app_environment" "env" {
  name                       = "cae-${var.prefix}-cp"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.law.id
  tags                       = var.tags
}

resource "azurerm_container_app" "api" {
  name                         = "ca-${var.prefix}-claimpilot"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = var.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.app.id]
  }

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.app.id
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  template {
    min_replicas = 1
    max_replicas = 5
    container {
      name   = "api"
      image  = var.image
      cpu    = 0.5
      memory = "1Gi"
      env {
        name  = "APP_ENV"
        value = "test" # switch to prod after the go-live checklist in the guide
      }
      env {
        name  = "AZURE_CLIENT_ID"
        value = azurerm_user_assigned_identity.app.client_id
      }
      env {
        name  = "AZURE_OPENAI_ENDPOINT"
        value = azurerm_cognitive_account.openai.endpoint
      }
      env {
        name  = "AZURE_OPENAI_DEPLOYMENT_FAST"
        value = azurerm_cognitive_deployment.fast.name
      }
      env {
        name  = "AZURE_OPENAI_DEPLOYMENT_REASONING"
        value = azurerm_cognitive_deployment.reasoning.name
      }
      env {
        name  = "AZURE_SEARCH_ENDPOINT"
        value = "https://${azurerm_search_service.search.name}.search.windows.net"
      }
      env {
        name  = "AUDIT_BLOB_ACCOUNT_URL"
        value = azurerm_storage_account.audit.primary_blob_endpoint
      }
      liveness_probe {
        transport = "HTTP"
        path      = "/healthz"
        port      = 8000
      }
    }
  }

  depends_on = [azurerm_role_assignment.acr_pull]
}
