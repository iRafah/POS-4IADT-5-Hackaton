# Arquivo Terraform de exemplo para teste
resource "aws_s3_bucket" "example" {
  bucket = "my-example-bucket"
}

resource "aws_db_instance" "example" {
  identifier = "example-db"
  engine     = "postgres"
  instance_class = "db.t3.micro"
}
