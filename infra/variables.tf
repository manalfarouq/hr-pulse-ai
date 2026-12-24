variable "resource_group_name" {
  description = "Groupe de ressources Azure du serveur SQL existant"
  type        = string
}

variable "sql_server_name" {
  description = "Nom du serveur Azure SQL existant"
  type        = string
}

variable "database_name" {
  description = "Nom de la base à créer. Le changer plus tard recrée la base."
  type        = string
}
