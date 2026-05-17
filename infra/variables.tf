variable "project" {
  type        = string
  default     = "reservation"
  description = "Project identifier used to name resources."
}

variable "domain_name" {
  type        = string
  default     = "maneeshonline.com"
  description = "Apex domain hosted in Route 53."
}

variable "path_prefix" {
  type        = string
  default     = "/reservation"
  description = "URL path under the domain that serves the app."
}

variable "lambda_zip" {
  type        = string
  default     = "../build/lambda.zip"
  description = "Path to the Lambda deployment package built by CI."
}

variable "log_retention_days" {
  type        = number
  default     = 30
  description = "CloudWatch log retention for the Lambda."
}
