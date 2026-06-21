terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.51"
    }
  }

  # Remote state stored in S3 with DynamoDB locking. The bucket and
  # table must exist before `terraform init` — see docs/SETUP.md.
  backend "s3" {
    bucket         = "maneeshonline-tfstate"
    key            = "reservation/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "maneeshonline-tflock"
    encrypt        = true
  }
}

# CloudFront and ACM certificates for CloudFront must live in us-east-1.
provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = {
      Project     = "reservation"
      Environment = "prod"
      ManagedBy   = "terraform"
      Owner       = "maneesh.s99@gmail.com"
    }
  }
}
