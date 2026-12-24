terraform {
  required_version = ">= 1.7"
  required_providers {
    azurerm = {
      source = "hashicorp/azurerm"
    }
  }
}

provider "azurerm" {
  features {}
}

# Serveur SQL partagé, créé en dehors de ce projet
data "azurerm_mssql_server" "formateur_server" {
  name                = var.sql_server_name
  resource_group_name = var.resource_group_name
}

resource "azurerm_mssql_database" "db_student" {
  name      = var.database_name
  server_id = data.azurerm_mssql_server.formateur_server.id

  # Configuration serverless : la base se met en pause quand elle ne sert pas
  sku_name                    = "GP_S_Gen5_1"
  min_capacity                = 0.5
  max_size_gb                 = 2
  auto_pause_delay_in_minutes = 15
}
