import express from 'express';
import {createServer} from 'http';
import {Server} from 'socket.io';
const app=express(); const server=createServer(app); const io=new Server(server,{cors:{origin:'*'}});
app.get('/',(_,res)=>res.send('Socket.IO chat running'));
io.on('connection',s=>{s.emit('system','connected'); s.on('chat',m=>io.emit('chat',m));});
server.listen(3002,()=>console.log('Chat socket http://localhost:3002'));
