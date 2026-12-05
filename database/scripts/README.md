# SQL scripts

Bu klasör SQL Server şema ve bakım scriptleri içindir.
Mevcut `HazineAI` veritabanındaki tabloları kontrol etmeden mevcut tabloları silen/değiştiren script çalıştırma.

Nakit akışı API'sinin beklediği tablo: `dbo.cash_transactions`
Beklenen alanlar: `transaction_date`, `currency`, `direction`, `amount`
`direction` değerleri: `IN` ve `OUT`.
