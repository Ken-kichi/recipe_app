provider "azurerm" {
  subscription_id = var.subscription_id
  features {
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
}

# resource group
resource "azurerm_resource_group" "arg" {
  name     = var.resource_group_name
  location = var.resource_group_location
}

resource "random_string" "suffix" {
  length  = 6
  upper   = false
  special = false
}

resource "azurerm_log_analytics_workspace" "log_analystic_workspace" {
  name                = "acctest-01"
  location            = azurerm_resource_group.arg.location
  resource_group_name = azurerm_resource_group.arg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_container_app_environment" "container_app_environment" {
  name                       = "Example-Environment"
  location                   = azurerm_resource_group.arg.location
  resource_group_name        = azurerm_resource_group.arg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.log_analystic_workspace.id
}

# container app front
resource "azurerm_container_app" "aca_frontend" {
  name                         = var.frontend_container_app_name
  container_app_environment_id = azurerm_container_app_environment.container_app_environment.id
  resource_group_name          = azurerm_resource_group.arg.name
  revision_mode                = "Single"

  template {
    container {
      name   = var.frontend_container_app_name
      image  = var.frontend_container_app_image
      cpu    = 0.25
      memory = "0.5Gi"
    }
  }
}

# container app backend
resource "azurerm_container_app" "aca_backend" {
  name                         = var.backend_container_app_name
  container_app_environment_id = azurerm_container_app_environment.container_app_environment.id
  resource_group_name          = azurerm_resource_group.arg.name
  revision_mode                = "Single"

  template {
    container {
      name   = var.backend_container_app_name
      image  = var.backend_container_app_image
      cpu    = 0.25
      memory = "0.5Gi"
    }
  }
}

# ACR
resource "azurerm_container_registry" "acr" {
  name                = "galleryacr${random_string.suffix.result}"
  resource_group_name = azurerm_resource_group.arg.name
  location            = azurerm_resource_group.arg.location
  sku                 = "Basic"
  admin_enabled       = true

}

#key vault

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "key_vault" {
  name                        = "keyvault"
  location                    = azurerm_resource_group.arg.location
  resource_group_name         = azurerm_resource_group.arg.name
  enabled_for_disk_encryption = true
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  soft_delete_retention_days  = 7
  purge_protection_enabled    = true

  sku_name = "standard"

  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id

    key_permissions = [
      "Get",
    ]

    secret_permissions = [
      "Get",
    ]

    storage_permissions = [
      "Get",
    ]
  }
}

#postgersql
resource "azurerm_virtual_network" "virtual_network" {
  name                = "virtual-network"
  location            = azurerm_resource_group.arg.location
  resource_group_name = azurerm_resource_group.arg.name
  address_space       = ["10.0.0.0/16"]
}

resource "azurerm_subnet" "subnet" {
  name                 = "subnet"
  resource_group_name  = azurerm_resource_group.arg.name
  virtual_network_name = azurerm_virtual_network.virtual_network.name
  address_prefixes     = ["10.0.2.0/24"]
  service_endpoints    = ["Microsoft.Storage"]
  delegation {
    name = "fs"
    service_delegation {
      name = "Microsoft.DBforPostgreSQL/flexibleServers"
      actions = [
        "Microsoft.Network/virtualNetworks/subnets/join/action",
      ]
    }
  }
}
resource "azurerm_private_dns_zone" "private_dns_zone" {
  name                = "example.postgres.database.azure.com"
  resource_group_name = azurerm_resource_group.arg.name
}

resource "azurerm_private_dns_zone_virtual_network_link" "private_dns_zone_virtual_network_link" {
  name                  = "private-dns-zone-virtual-network-link"
  private_dns_zone_name = azurerm_private_dns_zone.private_dns_zone.name
  virtual_network_id    = azurerm_virtual_network.virtual_network.id
  resource_group_name   = azurerm_resource_group.arg.name
  depends_on            = [azurerm_subnet.subnet]
}

resource "azurerm_postgresql_flexible_server" "postgresql_flexible_server" {
  name                          = "postgresql-flexible-server"
  resource_group_name           = azurerm_resource_group.arg.name
  location                      = azurerm_resource_group.arg.location
  version                       = "12"
  delegated_subnet_id           = azurerm_subnet.subnet.id
  private_dns_zone_id           = azurerm_private_dns_zone.private_dns_zone.id
  public_network_access_enabled = false
  administrator_login           = "psqladmin"
  administrator_password        = var.administrator_password
  zone                          = "1"

  storage_mb   = 32768
  storage_tier = "P4"

  sku_name   = "B_Standard_B1ms"
  depends_on = [azurerm_private_dns_zone_virtual_network_link.private_dns_zone_virtual_network_link]

}
