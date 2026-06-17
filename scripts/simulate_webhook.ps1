param(
    [string]$BaseUrl = "http://127.0.0.1:8095",
    [string]$Event = "payment.captured"
)

$body = @{
    event_type = $Event
    merchant_id = "MER_demo"
    site_id = "SITE-001"
    timestamp = (Get-Date).ToUniversalTime().ToString("o")
    payment = @{
        id = "TXN-DEMO-2500"
        amount = 25.00
        currency = "USD"
        status = "CAPTURED"
    }
    order = @{
        order_number = "ORD-DEMO-001"
        total = 25.00
        currency = "USD"
    }
} | ConvertTo-Json -Depth 6

Invoke-RestMethod -Method Post -Uri "$BaseUrl/webhook/globalpayments" `
    -ContentType "application/json" -Body $body
