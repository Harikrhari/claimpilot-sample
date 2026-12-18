output "api_url" { value = "https://${azurerm_container_app.api.ingress[0].fqdn}" }
output "front_door_url" { value = "https://${azurerm_cdn_frontdoor_endpoint.ep.host_name}" }
output "acr_login_server" { value = azurerm_container_registry.acr.login_server }
output "openai_endpoint" { value = azurerm_cognitive_account.openai.endpoint }
output "search_endpoint" { value = "https://${azurerm_search_service.search.name}.search.windows.net" }
output "audit_blob_url" { value = azurerm_storage_account.audit.primary_blob_endpoint }
output "app_identity_client_id" { value = azurerm_user_assigned_identity.app.client_id }
