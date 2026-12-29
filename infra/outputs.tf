output "server_address" {
  description = "Public HTTPS address of the server."
  value       = aws_apigatewayv2_api.server.api_endpoint
  sensitive   = true
}
