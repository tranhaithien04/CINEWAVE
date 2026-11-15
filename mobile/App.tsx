import React from 'react';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { NavigationContainer, createNavigationContainerRef } from '@react-navigation/native';
import { AuthProvider } from './src/context/auth-context';
import { CatalogProvider } from './src/context/catalog-context';
import { RootNavigator } from './src/navigation/RootNavigator';
import { ChatbotWidget } from './src/components/ChatbotWidget';

const navigationRef = createNavigationContainerRef();

export default function App() {
  return (
    <SafeAreaProvider>
      <StatusBar style="light" backgroundColor="#06070d" />
      <AuthProvider>
        <CatalogProvider>
          <NavigationContainer ref={navigationRef}>
            <>
              <RootNavigator />
              <ChatbotWidget navigationRef={navigationRef} />
            </>
          </NavigationContainer>
        </CatalogProvider>
      </AuthProvider>
    </SafeAreaProvider>
  );
}

