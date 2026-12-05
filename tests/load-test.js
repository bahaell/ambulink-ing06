
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
    vus: 50,
    duration: '30s',

    thresholds: {
        http_req_failed: ['rate<0.01'],
        http_req_duration: ['p(95)<1000'],
    },
};

const BASE_URL = 'http://localhost:8000';

export default function () {
    const ambulanceId = `AMB-${__VU}`;

    const location = {
        latitude: 36.8065 + Math.random() * 0.01,
        longitude: 10.1815 + Math.random() * 0.01,
    };

    const response = http.post(
        `${BASE_URL}/ambulances/${ambulanceId}/location`,
        JSON.stringify(location),
        {
            headers: {
                'Content-Type': 'application/json',
            },
        }
    );

    check(response, {
        'status is 200': (r) => r.status === 200,
    });

    sleep(3);
}
