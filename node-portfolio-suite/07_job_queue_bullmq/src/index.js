import { Queue, Worker } from 'bullmq';

const connection = {
  host: process.env.REDIS_HOST || '127.0.0.1',
  port: Number(process.env.REDIS_PORT || 6379),
};

const queue = new Queue('emails', { connection });

new Worker(
  'emails',
  async (job) => {
    console.log('processing', job.id, job.data);
  },
  { connection }
);

await queue.add('welcome', { to: 'demo@mail.com' });
console.log(`Job queued. Redis ${connection.host}:${connection.port}`);
