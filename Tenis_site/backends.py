from django.core.mail.backends.console import EmailBackend as ConsoleBackend

class UnwrappedConsoleEmailBackend(ConsoleBackend):
    def send_messages(self, email_messages):
        num_sent = 0
        for message in email_messages:
            # Get the standard email string representation
            msg_string = message.message().as_string()
            
            # Remove quoted-printable line breaks (= followed by a newline)
            unwrapped_string = msg_string.replace('=\n', '').replace('=\r\n', '')
            
            self.stream.write('%s\n' % unwrapped_string)
            self.stream.write('-' * 79)
            self.stream.write('\n')
            self.stream.flush()
            num_sent += 1
        return num_sent