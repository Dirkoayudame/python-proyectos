import express from 'express'; import jwt from 'jsonwebtoken'; import bcrypt from 'bcryptjs';
const app=express(); app.use(express.json()); const SECRET='dev-secret'; const users=[];
app.post('/register',async(req,res)=>{const {email,password}=req.body||{}; if(!email||!password) return res.status(400).json({error:'email/password required'}); if(users.find(u=>u.email===email)) return res.status(409).json({error:'exists'}); users.push({email,hash:await bcrypt.hash(password,10),role:'user'}); res.status(201).json({ok:true});});
app.post('/login',async(req,res)=>{const {email,password}=req.body||{}; const u=users.find(x=>x.email===email); if(!u||!(await bcrypt.compare(password,u.hash))) return res.status(401).json({error:'invalid'}); const token=jwt.sign({sub:u.email,role:u.role},SECRET,{expiresIn:'8h'}); res.json({token});});
app.get('/me',(req,res)=>{const auth=req.headers.authorization||''; const t=auth.replace('Bearer ',''); try{res.json(jwt.verify(t,SECRET));}catch{res.status(401).json({error:'unauthorized'});}});
app.listen(3003,()=>console.log('Auth API http://localhost:3003'));
