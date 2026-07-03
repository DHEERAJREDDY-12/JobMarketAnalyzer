"""
Kafka Producer for Job Market Sentiment Analyzer
Continuously generates job postings and streams them to Kafka
"""

from mock_data_generator_v2 import generate_job
import json
import time
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError
from config import KAFKA_CONFIG, DATA_GENERATION


class JobKafkaProducer:
    def __init__(self):
        self.producer = None
        self.total_sent = 0

    def create_producer(self):
        try:
            print("🔌 Connecting to Kafka...")

            self.producer = KafkaProducer(
                bootstrap_servers=KAFKA_CONFIG['bootstrap_servers'],
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3,
                max_in_flight_requests_per_connection=1
            )

            print(f"✅ Connected to Kafka at {KAFKA_CONFIG['bootstrap_servers']}")
            return True

        except Exception as e:
            print(f"❌ Error connecting to Kafka: {e}")
            return False

    def send_job_posting(self, job_posting):
        try:
            job_data = job_posting.copy()

            future = self.producer.send(
                KAFKA_CONFIG['topic_name'],
                value=job_data
            )

            record_metadata = future.get(timeout=10)

            self.total_sent += 1

            print(f"✅ Sent Job #{self.total_sent}: {job_data['company']} - {job_data['role']} - {job_data['salary']} LPA")
            print(f"   📍 Topic: {record_metadata.topic} | Partition: {record_metadata.partition} | Offset: {record_metadata.offset}")

            return True

        except KafkaError as e:
            print(f"❌ Kafka Error: {e}")
            return False
        except Exception as e:
            print(f"❌ Error sending job: {e}")
            return False

    def send_batch(self, batch_size=5):
        print(f"\n📦 Generating batch of {batch_size} job postings...")

        success_count = 0

        for _ in range(batch_size):
            job = generate_job()

            if self.send_job_posting(job):
                success_count += 1

            time.sleep(0.5)

        print(f"\n✅ Batch complete: {success_count}/{batch_size} jobs sent successfully")
        return success_count

    def start_streaming(self, interval_seconds=None, total_batches=None):

        if not self.create_producer():
            return

        interval = interval_seconds or DATA_GENERATION['interval_seconds']
        batch_size = DATA_GENERATION['batch_size']

        print("\n" + "=" * 60)
        print("🚀 Kafka Producer Started")
        print("=" * 60)

        batch_count = 0

        try:
            while True:
                batch_count += 1

                print(f"\n🔄 Batch #{batch_count} - {datetime.now()}")

                self.send_batch(batch_size)

                if total_batches and batch_count >= total_batches:
                    print("✅ Completed requested batches.")
                    break

                print(f"⏳ Waiting {interval} seconds...\n")
                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n⚠️ Stopped by user")

        finally:
            self.close()

    def close(self):
        if self.producer:
            print("\n🔌 Closing producer...")
            self.producer.flush()
            self.producer.close()
            print("✅ Producer closed")
            print(f"📊 Total jobs sent: {self.total_sent}")


def main():
    producer = JobKafkaProducer()
    producer.start_streaming()


if __name__ == "__main__":
    main()