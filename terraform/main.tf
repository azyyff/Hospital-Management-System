terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-1"
}

# ==================================================
# VPC
# ==================================================

resource "aws_vpc" "hospital_vpc" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "hospital-terraform-vpc"
  }
}

# ==================================================
# PUBLIC SUBNET
# ==================================================

resource "aws_subnet" "hospital_public_subnet" {
  vpc_id                  = aws_vpc.hospital_vpc.id
  cidr_block              = "10.20.1.0/24"
  availability_zone       = "ap-south-1a"
  map_public_ip_on_launch = true

  tags = {
    Name = "hospital-public-subnet"
  }
}

# ==================================================
# INTERNET GATEWAY
# ==================================================

resource "aws_internet_gateway" "hospital_igw" {
  vpc_id = aws_vpc.hospital_vpc.id

  tags = {
    Name = "hospital-internet-gateway"
  }
}

# ==================================================
# PUBLIC ROUTE TABLE
# ==================================================

resource "aws_route_table" "hospital_public_rt" {
  vpc_id = aws_vpc.hospital_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.hospital_igw.id
  }

  tags = {
    Name = "hospital-public-route-table"
  }
}

# ==================================================
# ROUTE TABLE ASSOCIATION
# ==================================================

resource "aws_route_table_association" "hospital_public_rta" {
  subnet_id      = aws_subnet.hospital_public_subnet.id
  route_table_id = aws_route_table.hospital_public_rt.id
}

# ==================================================
# APPLICATION SECURITY GROUP
# ==================================================

resource "aws_security_group" "hospital_app_sg" {
  name        = "hospital-app-sg"
  description = "Security group for Hospital Management System application"
  vpc_id      = aws_vpc.hospital_vpc.id

  # SSH
  ingress {
    description = "SSH access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # HTTP
  ingress {
    description = "HTTP web traffic"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # HTTPS
  ingress {
    description = "HTTPS web traffic"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Outbound
  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "hospital-app-sg"
  }
}

# ==================================================
# RHEL 9 APPLICATION SERVER
# ==================================================

resource "aws_instance" "hospital_app_server" {
  # RHEL 9.8 x86_64 - ap-south-1
  ami = "ami-017b4fa3558f4268e"

  # Free Tier eligible according to your AWS account
  instance_type = "t3.small"

  # Existing AWS key pair
  # Your local private key file is demo2.pem
  key_name = "demo2"

  # Deploy into our public subnet
  subnet_id = aws_subnet.hospital_public_subnet.id

  # Attach Hospital application security group
  vpc_security_group_ids = [
    aws_security_group.hospital_app_sg.id
  ]

  # Give the server a public IPv4 address
  associate_public_ip_address = true

  tags = {
    Name = "hospital-rhel9-server"
  }
}

# ==================================================
# OUTPUTS
# ==================================================

output "vpc_id" {
  value = aws_vpc.hospital_vpc.id
}

output "public_subnet_id" {
  value = aws_subnet.hospital_public_subnet.id
}

output "internet_gateway_id" {
  value = aws_internet_gateway.hospital_igw.id
}

output "route_table_id" {
  value = aws_route_table.hospital_public_rt.id
}

output "security_group_id" {
  value = aws_security_group.hospital_app_sg.id
}

output "ec2_instance_id" {
  value = aws_instance.hospital_app_server.id
}

output "ec2_public_ip" {
  value = aws_instance.hospital_app_server.public_ip
}

output "ec2_public_dns" {
  value = aws_instance.hospital_app_server.public_dns
}
