$body = @{username='admin'; password='admin123'}
$r = Invoke-RestMethod -Uri 'http://localhost:8000/token' -Method POST -Body $body -ContentType 'application/x-www-form-urlencoded'
$h = @{Authorization="Bearer $($r.access_token)"}

Write-Host "`n=== dashboard/stats ==="
Invoke-RestMethod -Uri 'http://localhost:8000/dashboard/stats' -Headers $h | ConvertTo-Json

Write-Host "`n=== agent-executions ==="
Invoke-RestMethod -Uri 'http://localhost:8000/agent-executions' -Headers $h | ConvertTo-Json

Write-Host "`n=== knowledge/stats ==="
Invoke-RestMethod -Uri 'http://localhost:8000/knowledge/stats' -Headers $h | ConvertTo-Json
