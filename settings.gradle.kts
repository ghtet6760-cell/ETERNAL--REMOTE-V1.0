pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "ETERNAL-REMOTE"

include(":app-controller", ":app-receiver")
include(
    ":core:common",
    ":core:network",
    ":core:security",
    ":core:designsystem",
    ":core:location",
    ":core:communication"
)

project(":app-controller").projectDir = file("android/app-controller")
project(":app-receiver").projectDir = file("android/app-receiver")

project(":core").projectDir = file("android/core")
project(":core:common").projectDir = file("android/core/common")
project(":core:network").projectDir = file("android/core/network")
project(":core:security").projectDir = file("android/core/security")
project(":core:designsystem").projectDir = file("android/core/designsystem")
project(":core:location").projectDir = file("android/core/location")
project(":core:communication").projectDir = file("android/core/communication")
