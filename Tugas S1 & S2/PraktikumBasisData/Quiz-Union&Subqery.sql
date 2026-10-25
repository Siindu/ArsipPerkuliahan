-- Tugas

-- Tampilkan data produk yang Suppliernya berasal dari negara Brazil

select * from Products

select * from Suppliers

select * from Products
where SupplierID in (
	select SupplierID from Suppliers
	where Country = 'Brazil'
)