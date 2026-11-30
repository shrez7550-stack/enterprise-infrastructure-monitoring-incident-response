variable "aws_region" {
  description = "AWS region used to provision infrastructure resources"
  type        = string
  default     = "ap-northeast-1"
}

variable "environment" {
  description = "Target deployment environment"
  type        = string
  default     = "prod"
}

variable "vpc_cidr" {
  description = "CIDR block for the enterprise VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "admin_cidr" {
  description = "Authorized administrative CIDR for SSH access"
  type        = string
  default     = "203.0.113.0/24"
}

variable "instance_type" {
  description = "EC2 instance sizing"
  type        = string
  default     = "t3.medium"
}

variable "ami_id" {
  description = "Ubuntu 24.04 LTS AMI ID compatible with the configured AWS region"
  type        = string
  default     = "ami-0d52744d6551d851e"
}
