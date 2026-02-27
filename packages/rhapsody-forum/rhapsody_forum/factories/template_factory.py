"""Template factory for forum notifications."""


class TemplateFactory:
    """Factory for forum template names."""

    def get_topic_reply_email_template(self) -> str:
        """Return the template used for topic reply emails."""
        return "RhapsodyForumBundle:Mail:topic_reply_email.txt.twig"
