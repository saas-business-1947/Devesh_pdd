import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.expirygo.app',
  appName: 'ExpiryGo',
  webDir: 'out',
  server: {
    androidScheme: 'http',
    url: 'http://localhost:3000',
    cleartext: true
  },
  android: {
    allowMixedContent: true
  }
};

export default config;
