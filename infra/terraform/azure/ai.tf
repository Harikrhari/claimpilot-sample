resource "azurerm_cognitive_account" "openai" {
  name                          = "oai-${var.prefix}-cp"
  location                      = azurerm_resource_group.rg.location
  resource_group_name           = azurerm_resource_group.rg.name
  kind                          = "OpenAI"
  sku_name                      = "S0"
  custom_subdomain_name         = "oai-${var.prefix}-cp"
  local_auth_enabled            = false # Entra ID only, no keys
  public_network_access_enabled = true  # set false and add a private endpoint for production
  tags                          = var.tags
}

resource "azurerm_cognitive_deployment" "fast" {
  name                 = "fast"
  cognitive_account_id = azurerm_cognitive_account.openai.id
  model {
    format  = "OpenAI"
    name    = var.openai_fast_model.name
    version = var.openai_fast_model.version
  }
  sku {
    name     = "GlobalStandard"
    capacity = 50
  }
}

resource "azurerm_cognitive_deployment" "reasoning" {
  name                 = "reasoning"
  cognitive_account_id = azurerm_cognitive_account.openai.id
  model {
    format  = "OpenAI"
    name    = var.openai_reasoning_model.name
    version = var.openai_reasoning_model.version
  }
  sku {
    name     = "GlobalStandard"
    capacity = 20
  }
}

resource "azurerm_search_service" "search" {
  name                          = "srch-${var.prefix}-cp"
  location                      = azurerm_resource_group.rg.location
  resource_group_name           = azurerm_resource_group.rg.name
  sku                           = "basic"
  local_authentication_enabled  = false
  public_network_access_enabled = true
  identity { type = "SystemAssigned" }
  tags = var.tags
}

resource "azurerm_role_assignment" "app_openai" {
  scope                = azurerm_cognitive_account.openai.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = azurerm_user_assigned_identity.app.principal_id
}

resource "azurerm_role_assignment" "app_search" {
  scope                = azurerm_search_service.search.id
  role_definition_name = "Search Index Data Reader"
  principal_id         = azurerm_user_assigned_identity.app.principal_id
}

# Lets the search service call the embedding model for integrated vectorization.
resource "azurerm_role_assignment" "search_openai" {
  scope                = azurerm_cognitive_account.openai.id
  role_definition_name = "Cognitive Services OpenAI User"
  principal_id         = azurerm_search_service.search.identity[0].principal_id
}

resource "azurerm_cognitive_deployment" "embedding" {
  name                 = "embedding"
  cognitive_account_id = azurerm_cognitive_account.openai.id
  model {
    format  = "OpenAI"
    name    = var.openai_embedding_model.name
    version = var.openai_embedding_model.version
  }
  sku {
    name     = "Standard"
    capacity = 50
  }
}
