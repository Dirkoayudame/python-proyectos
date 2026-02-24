import express from 'express'; import Database from 'better-sqlite3';
const db=new Database('shop.db'); db.exec('CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,name TEXT,price REAL,stock INTEGER);');
const app=express(); app.use(express.json());
app.get('/products',(_,res)=>res.json(db.prepare('SELECT * FROM products ORDER BY id DESC').all()));
app.post('/products',(req,res)=>{const {name,price,stock}=req.body||{}; if(!name) return res.status(400).json({error:'name required'}); const info=db.prepare('INSERT INTO products(name,price,stock) VALUES (?,?,?)').run(name,price||0,stock||0); res.status(201).json({id:info.lastInsertRowid});});
app.listen(3004,()=>console.log('Ecommerce API http://localhost:3004'));
