/**
 * Shared Framer Motion animation variants used across marketing pages.
 */

/** Fade-in with upward slide, triggered on scroll into viewport. */
export const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};
