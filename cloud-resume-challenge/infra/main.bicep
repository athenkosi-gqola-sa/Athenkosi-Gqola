@description('Azure region for the resources. Confirm service availability in this region before deployment.')
param location string = resourceGroup().location

@description('Globally unique lowercase name, 3-24 characters.')
@minLength(3)
@maxLength(24)
param staticStorageName string

@description('Globally unique lowercase name, 3-24 characters.')
@minLength(3)
@maxLength(24)
param functionStorageName string

@description('Globally unique lowercase name for the Cosmos DB account.')
@minLength(3)
@maxLength(44)
param cosmosAccountName string

@description('Globally unique lowercase name for the Function App.')
param functionAppName string

@description('Name for the Linux Consumption hosting plan.')
param appServicePlanName string

param pythonVersion string = '3.11'

var cosmosDatabaseName = 'resume'
var cosmosContainerName = 'visitorCounts'

resource staticStorage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: staticStorageName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
  properties: {
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    staticWebsite: {
      enabled: true
      indexDocument: 'index.html'
      error404Document: '404.html'
    }
  }
}

resource functionStorage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: functionStorageName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
  properties: {
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
  }
}

resource cosmos 'Microsoft.DocumentDB/databaseAccounts@2024-05-15' = {
  name: cosmosAccountName
  location: location
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    locations: [
      {
        locationName: location
        failoverPriority: 0
        isZoneRedundant: false
      }
    ]
    capabilities: [
      {
        name: 'EnableServerless'
      }
    ]
    consistencyPolicy: {
      defaultConsistencyLevel: 'Session'
    }
    publicNetworkAccess: 'Enabled'
  }
}

resource resumeDatabase 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases@2024-05-15' = {
  parent: cosmos
  name: cosmosDatabaseName
  properties: {
    resource: {
      id: cosmosDatabaseName
    }
  }
}

resource visitorContainer 'Microsoft.DocumentDB/databaseAccounts/sqlDatabases/containers@2024-05-15' = {
  parent: resumeDatabase
  name: cosmosContainerName
  properties: {
    resource: {
      id: cosmosContainerName
      partitionKey: {
        paths: [
          '/partitionKey'
        ]
        kind: 'Hash'
      }
    }
  }
}

resource functionPlan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: appServicePlanName
  location: location
  kind: 'linux'
  sku: {
    name: 'Y1'
    tier: 'Dynamic'
  }
  properties: {
    reserved: true
  }
}

var functionStorageKey = listKeys(functionStorage.id, '2023-05-01').keys[0].value
var functionStorageConnection = 'DefaultEndpointsProtocol=https;AccountName=${functionStorage.name};AccountKey=${functionStorageKey};EndpointSuffix=${environment().suffixes.storage}'
var cosmosKey = listKeys(cosmos.id, '2024-05-15').primaryMasterKey
var cosmosConnection = 'AccountEndpoint=${cosmos.properties.documentEndpoint};AccountKey=${cosmosKey};'

resource functionApp 'Microsoft.Web/sites@2023-12-01' = {
  name: functionAppName
  location: location
  kind: 'functionapp,linux'
  properties: {
    serverFarmId: functionPlan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'Python|${pythonVersion}'
      appSettings: [
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: 'python'
        }
        {
          name: 'WEBSITE_RUN_FROM_PACKAGE'
          value: '1'
        }
        {
          name: 'AzureWebJobsStorage'
          value: functionStorageConnection
        }
        {
          name: 'COSMOS_DB_CONNECTION_STRING'
          value: cosmosConnection
        }
        {
          name: 'COSMOS_DB_DATABASE'
          value: cosmosDatabaseName
        }
        {
          name: 'COSMOS_DB_CONTAINER'
          value: cosmosContainerName
        }
        {
          name: 'ALLOWED_ORIGIN'
          value: staticStorage.properties.primaryEndpoints.web
        }
      ]
    }
  }
  dependsOn: [
    visitorContainer
  ]
}

output staticWebsiteUrl string = staticStorage.properties.primaryEndpoints.web
output visitorApiUrl string = 'https://${functionApp.properties.defaultHostName}/api/visitor-count'
output cosmosDatabase string = cosmosDatabaseName
output cosmosContainer string = cosmosContainerName
