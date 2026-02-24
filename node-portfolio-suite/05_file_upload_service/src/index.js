import express from 'express'; import multer from 'multer';
const up=multer({dest:'uploads/'}); const app=express();
app.post('/upload',up.single('file'),(req,res)=>res.json({ok:true,file:req.file?.filename}));
app.listen(3005,()=>console.log('Upload service http://localhost:3005'));
