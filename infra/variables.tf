variable "alert_email" {
  description = "Email address that receives the cost alerts."
  type        = string
}

variable "time_zone" {
  description = "Time zone of the user, such as Europe/Madrid."
  type        = string
  sensitive   = true
}
