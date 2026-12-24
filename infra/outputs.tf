output "sql_server_fqdn" {
  description = "Adresse du serveur, à placer dans DATABASE_URL"
  value       = data.azurerm_mssql_server.formateur_server.fully_qualified_domain_name
}

output "database_name" {
  description = "Nom de la base créée"
  value       = azurerm_mssql_database.db_student.name
}
