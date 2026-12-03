#!/usr/bin/env python3

import subprocess
from unittest import TestCase, main

PORTS = ((443, None), (25, 'smtp'), (465, None), (587, 'smtp'),
         (993, None), (143, 'imap'), (995, None), (110, 'pop3'))


class TLSTests(TestCase):
    def test_hybrid_key_exchange(self):
        for port, protocol in PORTS:
            with self.subTest(port=port):
                self.handshake(port, protocol, 'X25519MLKEM768')

    def test_classical_fallback(self):
        for port, protocol in PORTS:
            with self.subTest(port=port):
                self.handshake(port, protocol, 'X25519')

    def handshake(self, port, protocol, group):
        command = [
            'docker', 'compose', '-f', 'tests/compose/core/docker-compose.yml',
            'exec', '-T', 'front', 'openssl', 's_client', '-brief', '-tls1_3',
            '-connect', f'127.0.0.1:{port}', '-servername', 'localhost', '-groups', group,
        ]
        if protocol:
            command.extend(['-starttls', protocol])
        result = subprocess.run(command, input='', capture_output=True, text=True, timeout=30)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn('Protocol version: TLSv1.3', output)
        self.assertRegex(output, rf'(?:Negotiated TLS1\.3 group|Peer Temp Key):\s+{group}\b')


if __name__ == '__main__':
    main()
