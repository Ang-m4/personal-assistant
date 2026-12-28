terraform {
  backend "s3" {
    key          = "personal-assistant/terraform.tfstate"
    region       = "us-east-1"
    use_lockfile = true
  }
}
