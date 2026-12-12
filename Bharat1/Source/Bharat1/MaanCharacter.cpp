// Fill out your copyright notice in the Description page of Project Settings.


#include "MaanCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"

// Sets default values
AMaanCharacter::AMaanCharacter()
{
 	// Set this character to call Tick() every frame.  You can turn this off to improve performance if you don't need it.
	PrimaryActorTick.bCanEverTick = true;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0.f, 0.f, 60.f));
	Camera->bUsePawnControlRotation = true;

}

// Called when the game starts or when spawned
void AMaanCharacter::BeginPlay()
{
	Super::BeginPlay();

	UE_LOG(LogTemp, Warning, TEXT("Maan is ready!"));
}

// Called every frame
void AMaanCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC) return;

	// Move with W A S D
	if (PC->IsInputKeyDown(EKeys::W)) AddMovementInput(GetActorForwardVector(), 1.f);
	if (PC->IsInputKeyDown(EKeys::S)) AddMovementInput(GetActorForwardVector(), -1.f);
	if (PC->IsInputKeyDown(EKeys::D)) AddMovementInput(GetActorRightVector(), 1.f);
	if (PC->IsInputKeyDown(EKeys::A)) AddMovementInput(GetActorRightVector(), -1.f);

	// Look with the mouse
	float MouseX, MouseY;
	PC->GetInputMouseDelta(MouseX, MouseY);
	AddControllerYawInput(MouseX);
	AddControllerPitchInput(-MouseY);
}

// Called to bind functionality to input
void AMaanCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

}

