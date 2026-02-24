import express from 'express';
const app = express(); app.use(express.json());
let items = [{id:1,name:'demo task'}];
app.get('/health',(_,res)=>res.json({ok:true,service:'crud-api'}));
app.get('/items',(_,res)=>res.json(items));
app.post('/items',(req,res)=>{const name=(req.body?.name||'').trim(); if(!name) return res.status(400).json({error:'name required'}); const item={id:Date.now(),name}; items.push(item); res.status(201).json(item);});
app.put('/items/:id',(req,res)=>{const id=Number(req.params.id); const item=items.find(i=>i.id===id); if(!item) return res.status(404).json({error:'not found'}); item.name=(req.body?.name||item.name).trim(); res.json(item);});
app.delete('/items/:id',(req,res)=>{items=items.filter(i=>i.id!==Number(req.params.id)); res.status(204).send();});
app.listen(3001,()=>console.log('CRUD API http://localhost:3001'));
