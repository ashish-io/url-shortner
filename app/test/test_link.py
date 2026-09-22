def test_short_link_creation_sucess(authenticated_test_client):

  correct_data = {
    "long_url":"This is very long url",
    }

  response = authenticated_test_client.post("/link/shortern", json = correct_data)

  assert response.status_code == 201



 
  
