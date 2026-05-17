output "app_url" {
  description = "Public URL of the reservation app."
  value       = "https://${var.domain_name}${var.path_prefix}/"
}

output "cloudfront_distribution_id" {
  value = aws_cloudfront_distribution.app.id
}

output "frontend_bucket" {
  value = aws_s3_bucket.frontend.bucket
}

output "lambda_function_name" {
  value = aws_lambda_function.api.function_name
}

output "api_gateway_endpoint" {
  description = "Internal API Gateway endpoint (not user-facing)."
  value       = aws_apigatewayv2_api.api.api_endpoint
}
