output "api_handler_function_arn" {
  description = "API handler Lambda function ARN"
  value       = aws_lambda_function.api_handler.arn
}

output "api_handler_function_name" {
  description = "API handler Lambda function name"
  value       = aws_lambda_function.api_handler.function_name
}

output "image_processor_function_arn" {
  description = "Image processor Lambda function ARN"
  value       = aws_lambda_function.image_processor.arn
}

output "scheduled_task_function_arn" {
  description = "Scheduled task Lambda function ARN"
  value       = aws_lambda_function.scheduled_task.arn
}
