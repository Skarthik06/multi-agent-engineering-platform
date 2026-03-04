import sys
from redis import Redis
from rq import Worker, Queue

import os

listen = ['default']
redis_url = os.getenv('REDIS_URL', 'redis://redis:6379/0')

def start_worker():
    conn = Redis.from_url(redis_url)
    queues = [Queue(name, connection=conn) for name in listen]
    worker = Worker(queues, connection=conn)
    worker.work()

if __name__ == '__main__':
    start_worker()
