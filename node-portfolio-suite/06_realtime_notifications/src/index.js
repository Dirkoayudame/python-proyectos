import express from 'express'; const app=express();
let clients=[];
app.get('/events',(req,res)=>{res.set({'Content-Type':'text/event-stream','Cache-Control':'no-cache','Connection':'keep-alive'}); res.flushHeaders(); clients.push(res); req.on('close',()=>clients=clients.filter(c=>c!==res));});
app.post('/notify',express.json(),(req,res)=>{const msg=req.body?.message||'ping'; clients.forEach(c=>c.write(`data: ${JSON.stringify({message:msg,ts:Date.now()})}\n\n`)); res.json({sent:clients.length});});
app.listen(3006,()=>console.log('SSE notify http://localhost:3006'));
