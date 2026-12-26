import type { Metadata } from "next";
import { company } from "@/src/config/company";
import { hanFont, mainFont } from "@/src/lib/fonts";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL("https://trieuhymedia.net"),
  title: {
    default: "TRIEU HY MEDIA | Advertising Company in Da Nang",
    template: "%s",
  },
  description:
    `Official website of ${company.legalNameEn}, a legally registered advertising company based in Da Nang, Vietnam.`,
  applicationName: "TRIEU HY MEDIA",
  authors: [{ name: company.legalNameEn }],
  creator: company.legalNameEn,
  publisher: company.legalNameEn,
  category: "business",
  keywords: ["TRIEU HY MEDIA", "advertising company Da Nang", "advertising services Vietnam", "CocoDrama", "Hy Garden"],
  robots: {
    index: true,
    follow: true,
    googleBot: { index: true, follow: true, "max-image-preview": "large", "max-snippet": -1, "max-video-preview": -1 },
  },
  formatDetection: { email: false, address: false, telephone: false },
  icons: {
    icon: [{ url: "/company-logo.png", sizes: "688x626", type: "image/png" }],
    shortcut: "/company-logo.png",
    apple: [{ url: "/company-logo.png", sizes: "688x626", type: "image/png" }],
  },
  manifest: "/manifest.webmanifest",
  openGraph: {
    type: "website",
    siteName: "TRIEU HY MEDIA",
    title: "TRIEU HY MEDIA | Advertising Company in Da Nang",
    description:
      `Official website of ${company.legalNameEn}, a legally registered advertising company based in Da Nang, Vietnam.`,
    url: "https://trieuhymedia.net/en",
    images: [{ url: "/hy-garden/trieu-hy-office.jpg", width: 1448, height: 1086, alt: "TRIỆU HỶ MEDIA office in Da Nang." }],
  },
  twitter: {
    card: "summary_large_image",
    title: "TRIEU HY MEDIA | Advertising Company in Da Nang",
    description:
      `Official website of ${company.legalNameEn}, a legally registered advertising company based in Da Nang, Vietnam.`,
    images: ["/hy-garden/trieu-hy-office.jpg"],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://www.google.com" crossOrigin="anonymous" />
      </head>
      <body className={`${mainFont.variable} ${hanFont.variable}`}>{children}</body>
    </html>
  );
}
