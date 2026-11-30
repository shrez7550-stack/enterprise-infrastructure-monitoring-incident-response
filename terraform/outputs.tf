output "vpc_id" {
  description = "The ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "Edge public subnet ID"
  value       = aws_subnet.public_1a.id
}

output "private_app_subnet_id" {
  description = "Application private subnet ID"
  value       = aws_subnet.private_app_1a.id
}

output "private_db_subnet_id" {
  description = "Database private subnet ID"
  value       = aws_subnet.private_db_1a.id
}

output "edge_proxy_public_ip" {
  description = "Public IP of Edge Proxy server"
  value       = aws_instance.edge_proxy.public_ip
}
